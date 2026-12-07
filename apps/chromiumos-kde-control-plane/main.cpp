#include <KAboutData>
#include <KLocalizedString>

#include <QApplication>
#include <QFile>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QLabel>
#include <QMessageBox>
#include <QTreeWidget>
#include <QStandardPaths>
#include <stdexcept>
#include <QVBoxLayout>
#include <QWidget>

namespace
{
QString metadataPath(const QString &name)
{
    const auto installed = QStandardPaths::locate(
        QStandardPaths::GenericDataLocation,
        QStringLiteral("chromiumos-kde-control-plane/") + name,
        QStandardPaths::LocateFile);
    if (!installed.isEmpty()) {
        return installed;
    }
    return QCoreApplication::applicationDirPath() + QStringLiteral("/") + name;
}

QJsonObject loadObject(const QString &path)
{
    QFile file(path);
    if (!file.open(QIODevice::ReadOnly)) {
        throw std::runtime_error(QStringLiteral("Cannot open %1: %2")
                                     .arg(path, file.errorString())
                                     .toStdString());
    }

    QJsonParseError error{};
    const auto document = QJsonDocument::fromJson(file.readAll(), &error);
    if (error.error != QJsonParseError::NoError || !document.isObject()) {
        throw std::runtime_error(QStringLiteral("Invalid JSON in %1: %2")
                                     .arg(path, error.errorString())
                                     .toStdString());
    }
    return document.object();
}

void addEngine(QTreeWidget *tree, const QString &kind, const QJsonObject &entry,
               const QString &adapterKey)
{
    const auto adapter = entry.value(adapterKey).toObject();
    auto *item = new QTreeWidgetItem(tree);
    item->setText(0, kind);
    item->setText(1, entry.value(QStringLiteral("name")).toString());
    item->setText(2, entry.value(QStringLiteral("status")).toString());
    item->setText(3, entry.value(QStringLiteral("source")).toObject()
                         .value(QStringLiteral("canonical_url")).toString());
    item->setToolTip(1, adapter.value(QStringLiteral("role")).toString());
}
}

int main(int argc, char **argv)
{
    QApplication app(argc, argv);
    KAboutData aboutData(QStringLiteral("chromiumos-kde-control-plane"),
                         i18n("ChromiumOS KDE Control Plane"),
                         QStringLiteral("0.1.0"),
                         i18n("Read-only Chromium and ChromiumOS integration metadata viewer."),
                         KAboutLicense::GPL_V3);
    KAboutData::setApplicationData(aboutData);

    try {
        const auto kde = loadObject(metadataPath(QStringLiteral("kde-source-engines.json")));
        const auto qt = loadObject(metadataPath(QStringLiteral("qt-source-engines.json")));
        const auto kport = loadObject(metadataPath(QStringLiteral("kport.json")));

        QWidget window;
        window.setWindowTitle(i18n("ChromiumOS Stage3 — KDE Integration Explorer"));
        window.resize(1000, 560);
        auto *layout = new QVBoxLayout(&window);
        auto *notice = new QLabel(
            i18n("Read-only metadata view. This prototype does not fetch source, run build "
                 "commands, install packages, or modify devices, firmware, partitions, or boot policy."));
        notice->setWordWrap(true);
        layout->addWidget(notice);

        auto *tree = new QTreeWidget;
        tree->setColumnCount(4);
        tree->setHeaderLabels({i18n("Integration"), i18n("Name"), i18n("Status"), i18n("Canonical source")});
        tree->setAlternatingRowColors(true);
        layout->addWidget(tree);

        for (const auto &value : kde.value(QStringLiteral("engines")).toArray()) {
            addEngine(tree, i18n("KDE engine"), value.toObject(), QStringLiteral("kde_adapter"));
        }
        for (const auto &value : qt.value(QStringLiteral("engines")).toArray()) {
            addEngine(tree, i18n("Qt engine"), value.toObject(), QStringLiteral("qt_adapter"));
        }

        const auto kportEntry = kport.value(QStringLiteral("integration")).toObject();
        auto *kportItem = new QTreeWidgetItem(tree);
        kportItem->setText(0, i18n("Package integration"));
        kportItem->setText(1, kportEntry.value(QStringLiteral("name")).toString());
        kportItem->setText(2, kportEntry.value(QStringLiteral("status")).toString());
        kportItem->setText(3, kportEntry.value(QStringLiteral("repository")).toString());

        tree->resizeColumnToContents(0);
        tree->resizeColumnToContents(1);
        tree->resizeColumnToContents(2);
        window.show();
        return app.exec();
    } catch (const std::exception &error) {
        QMessageBox::critical(nullptr, i18n("Metadata loading failed"),
                              QString::fromUtf8(error.what()));
        return 1;
    }
}
